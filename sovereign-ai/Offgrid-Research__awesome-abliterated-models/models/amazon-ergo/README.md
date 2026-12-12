[← Model hub](../../README.md#at-a-glance)

# Amazon Ergo

**To be tested.** Amazon Ergo is listed for comparison without a score. The downloads below are Amazon's original releases, not abliterated builds.

| Original weights | Format |
|:--|:--|
| [Amazon-FMR/Ergo](https://huggingface.co/Amazon-FMR/Ergo) | MXFP4 |
| [Amazon-FMR/Ergo-mxfp8](https://huggingface.co/Amazon-FMR/Ergo-mxfp8) | MXFP8 |
| [Amazon-FMR/Ergo-bf16](https://huggingface.co/Amazon-FMR/Ergo-bf16) | BF16 |

Amazon lists **1.1T total parameters, 55B active per token, and a 1M-token context window** in its [model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html).

## What it’s designed for

Amazon targets software engineering and long-running coding agents. Try the original release on a multi-file bug fix or a change that requires reading a repo, making a patch and running its tests. Judge it by whether the fix passes and how many corrections you need to make. This is a candidate use case, not a score for an edited Ergo build.
